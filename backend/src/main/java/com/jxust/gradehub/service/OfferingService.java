package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.domain.ClassGroup;
import com.jxust.gradehub.domain.Course;
import com.jxust.gradehub.domain.CourseOffering;
import com.jxust.gradehub.domain.Enrollment;
import com.jxust.gradehub.domain.GradeStatus;
import com.jxust.gradehub.domain.Student;
import com.jxust.gradehub.domain.Teacher;
import com.jxust.gradehub.dto.OfferingDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.CourseRepository;
import com.jxust.gradehub.repository.EnrollmentRepository;
import com.jxust.gradehub.repository.StudentRepository;
import com.jxust.gradehub.repository.TeacherRepository;
import com.jxust.gradehub.security.AuthUser;
import jakarta.persistence.criteria.Join;
import jakarta.persistence.criteria.Predicate;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
public class OfferingService {

    private static final Pattern SEMESTER_PATTERN = Pattern.compile("^\\d{4}-\\d{4}-[12]$");

    private final CourseOfferingRepository offeringRepository;
    private final CourseRepository courseRepository;
    private final TeacherRepository teacherRepository;
    private final ClassGroupRepository classGroupRepository;
    private final StudentRepository studentRepository;
    private final EnrollmentRepository enrollmentRepository;

    @Transactional(readOnly = true)
    public List<OfferingDtos.OfferingView> list(String keyword, String semester, Long teacherId, Long majorId,
                                                Long classId, Long courseId, GradeStatus gradeStatus) {
        String query = keyword == null ? null : keyword.trim().toLowerCase(Locale.ROOT);
        var specification = (org.springframework.data.jpa.domain.Specification<CourseOffering>) (root, cq, cb) -> {
            List<Predicate> predicates = new ArrayList<>();
            Join<CourseOffering, Course> courseJoin = root.join("course");
            Join<CourseOffering, Teacher> teacherJoin = root.join("teacher");
            Join<CourseOffering, ClassGroup> classJoin = root.join("classGroup");
            Join<ClassGroup, com.jxust.gradehub.domain.Major> majorJoin = classJoin.join("major");
            if (query != null && !query.isEmpty()) {
                String like = "%" + query + "%";
                predicates.add(cb.or(
                        cb.like(cb.lower(courseJoin.get("name")), like),
                        cb.like(cb.lower(courseJoin.get("code")), like),
                        cb.like(cb.lower(teacherJoin.get("user").get("realName")), like),
                        cb.like(cb.lower(classJoin.get("name")), like)
                ));
            }
            if (semester != null && !semester.isBlank()) {
                predicates.add(cb.equal(root.get("semester"), semester.trim()));
            }
            if (teacherId != null) {
                predicates.add(cb.equal(teacherJoin.get("id"), teacherId));
            }
            if (majorId != null) {
                predicates.add(cb.equal(majorJoin.get("id"), majorId));
            }
            if (classId != null) {
                predicates.add(cb.equal(classJoin.get("id"), classId));
            }
            if (courseId != null) {
                predicates.add(cb.equal(courseJoin.get("id"), courseId));
            }
            if (gradeStatus != null) {
                predicates.add(cb.equal(root.get("gradeStatus"), gradeStatus));
            }
            return cb.and(predicates.toArray(new Predicate[0]));
        };
        return offeringRepository.findAll(specification,
                        org.springframework.data.domain.Sort.by("semester").descending()
                                .and(org.springframework.data.domain.Sort.by("id").descending()))
                .stream().map(this::toView).toList();
    }

    @Transactional(readOnly = true)
    public List<OfferingDtos.OfferingView> listForTeacher(AuthUser principal) {
        Teacher teacher = teacherRepository.findByUserId(principal.id())
                .orElseThrow(() -> new BusinessException("教师档案不存在"));
        return offeringRepository.findByTeacherUserIdOrderBySemesterDescIdDesc(principal.id()).stream()
                .map(this::toView)
                .toList();
    }

    @Transactional(readOnly = true)
    public OfferingDtos.OfferingView getView(Long id) {
        CourseOffering offering = offeringRepository.findDetailed(id)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        return toView(offering);
    }

    @Transactional
    public OfferingDtos.OfferingView create(OfferingDtos.OfferingCreateRequest request) {
        Course course = courseRepository.findById(request.courseId())
                .orElseThrow(() -> new BusinessException("课程不存在"));
        Teacher teacher = teacherRepository.findById(request.teacherId())
                .orElseThrow(() -> new BusinessException("授课教师不存在"));
        ClassGroup classGroup = classGroupRepository.findById(request.classId())
                .orElseThrow(() -> new BusinessException("授课班级不存在"));
        String semester = request.semester().trim();
        validateSemester(semester);
        validateWeight(request.regularWeight());
        if (offeringRepository.existsByCourseIdAndClassGroupIdAndSemester(
                course.getId(), classGroup.getId(), semester)) {
            throw new BusinessException("该班级在此学期已存在同一课程的教学班");
        }

        CourseOffering offering = new CourseOffering();
        offering.setCourse(course);
        offering.setTeacher(teacher);
        offering.setClassGroup(classGroup);
        offering.setSemester(semester);
        offering.setSchedule(normalize(request.schedule()));
        offering.setLocation(normalize(request.location()));
        offering.setCapacity(request.capacity());
        offering.setRegularWeight(request.regularWeight());
        offering.setGradeStatus(GradeStatus.DRAFT);
        offeringRepository.save(offering);
        syncStudentsInternal(offering);
        return toView(offering);
    }

    @Transactional
    public OfferingDtos.OfferingView update(Long id, OfferingDtos.OfferingUpdateRequest request) {
        CourseOffering offering = offeringRepository.findDetailed(id)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        if (offering.getGradeStatus() != GradeStatus.DRAFT) {
            throw new BusinessException("已提交或已发布的成绩不可修改教学班信息");
        }
        Teacher teacher = teacherRepository.findById(request.teacherId())
                .orElseThrow(() -> new BusinessException("授课教师不存在"));
        validateWeight(request.regularWeight());
        long rosterSize = enrollmentRepository.countByOfferingId(id);
        if (request.capacity() < rosterSize) {
            throw new BusinessException("容量不能小于当前选课人数（" + rosterSize + "）");
        }
        BigDecimal oldWeight = offering.getRegularWeight();
        offering.setTeacher(teacher);
        offering.setSchedule(normalize(request.schedule()));
        offering.setLocation(normalize(request.location()));
        offering.setCapacity(request.capacity());
        offering.setRegularWeight(request.regularWeight());
        if (oldWeight.compareTo(request.regularWeight()) != 0) {
            List<Enrollment> enrollments = enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(id);
            for (Enrollment enrollment : enrollments) {
                recalculate(enrollment, request.regularWeight());
            }
        }
        return toView(offering);
    }

    @Transactional
    public void delete(Long id) {
        CourseOffering offering = offeringRepository.findById(id)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        if (offering.getGradeStatus() != GradeStatus.DRAFT) {
            throw new BusinessException("已提交或已发布的成绩不可删除");
        }
        List<Enrollment> enrollments = enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(id);
        enrollmentRepository.deleteAll(enrollments);
        offeringRepository.delete(offering);
    }

    @Transactional
    public OfferingDtos.SyncResult syncStudents(Long id) {
        CourseOffering offering = offeringRepository.findDetailed(id)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        if (offering.getGradeStatus() != GradeStatus.DRAFT) {
            throw new BusinessException("成绩已提交，不能再同步学生名单");
        }
        int added = syncStudentsInternal(offering);
        return new OfferingDtos.SyncResult(added, (int) enrollmentRepository.countByOfferingId(id));
    }

    private int syncStudentsInternal(CourseOffering offering) {
        List<Student> students = studentRepository.findByClassGroupIdOrderByStudentNoAsc(offering.getClassGroup().getId());
        Set<Long> enrolled = new HashSet<>();
        for (Enrollment enrollment : enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(offering.getId())) {
            enrolled.add(enrollment.getStudent().getId());
        }
        List<Enrollment> toAdd = new ArrayList<>();
        for (Student student : students) {
            if (!enrolled.contains(student.getId())) {
                Enrollment enrollment = new Enrollment();
                enrollment.setOffering(offering);
                enrollment.setStudent(student);
                toAdd.add(enrollment);
            }
        }
        if (toAdd.isEmpty()) {
            return 0;
        }
        if (students.size() > offering.getCapacity()) {
            throw new BusinessException("班级人数超过教学班容量，请先调整容量");
        }
        enrollmentRepository.saveAll(toAdd);
        return toAdd.size();
    }

    private static void recalculate(Enrollment enrollment, BigDecimal regularWeight) {
        if (enrollment.getRegularScore() != null && enrollment.getExamScore() != null) {
            BigDecimal finalScore = GradeCalculator.calculateFinal(
                    enrollment.getRegularScore(), enrollment.getExamScore(), regularWeight);
            enrollment.setFinalScore(finalScore);
            enrollment.setGradePoint(GradeCalculator.gradePoint(finalScore));
            enrollment.setLetterGrade(GradeCalculator.letterGrade(finalScore));
        }
    }

    public OfferingDtos.OfferingView toView(CourseOffering offering) {
        List<Enrollment> enrollments = enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(offering.getId());
        int total = enrollments.size();
        List<BigDecimal> finals = enrollments.stream()
                .map(Enrollment::getFinalScore).filter(java.util.Objects::nonNull).toList();
        long passCount = finals.stream().filter(GradeCalculator::isPass).count();
        BigDecimal average = finals.isEmpty() ? null
                : finals.stream().reduce(BigDecimal.ZERO, BigDecimal::add)
                .divide(BigDecimal.valueOf(finals.size()), 1, RoundingMode.HALF_UP);
        BigDecimal passRate = finals.isEmpty() ? null : GradeCalculator.ratio(passCount, finals.size());
        return new OfferingDtos.OfferingView(
                offering.getId(), offering.getCourse().getId(), offering.getCourse().getCode(),
                offering.getCourse().getName(), offering.getCourse().getCategory(),
                offering.getCourse().getCredits(), offering.getCourse().getHours(),
                offering.getTeacher().getId(), offering.getTeacher().getTeacherNo(),
                offering.getTeacher().getUser().getRealName(), offering.getClassGroup().getId(),
                offering.getClassGroup().getName(), offering.getClassGroup().getMajor().getName(),
                offering.getSemester(), offering.getSchedule(), offering.getLocation(),
                offering.getCapacity(), offering.getRegularWeight(), offering.getGradeStatus(),
                total, finals.size(), average, passRate, offering.getCreatedAt()
        );
    }

    private static void validateSemester(String semester) {
        if (!SEMESTER_PATTERN.matcher(semester).matches()) {
            throw new BusinessException("学期格式应为 2026-2027-1");
        }
    }

    private static void validateWeight(BigDecimal weight) {
        if (weight == null || weight.compareTo(BigDecimal.ZERO) < 0 || weight.compareTo(BigDecimal.ONE) > 0) {
            throw new BusinessException("平时成绩比例需在 0 到 1 之间");
        }
    }

    private static String normalize(String value) {
        return value == null || value.isBlank() ? null : value.trim();
    }
}
