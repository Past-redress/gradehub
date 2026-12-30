package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.domain.Enrollment;
import com.jxust.gradehub.domain.GradeStatus;
import com.jxust.gradehub.domain.Student;
import com.jxust.gradehub.dto.TranscriptDtos;
import com.jxust.gradehub.repository.EnrollmentRepository;
import com.jxust.gradehub.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class TranscriptService {

    private final StudentRepository studentRepository;
    private final EnrollmentRepository enrollmentRepository;

    @Transactional(readOnly = true)
    public Student requireStudent(Long userId) {
        return studentRepository.findByUserId(userId)
                .orElseThrow(() -> new BusinessException("学生档案不存在"));
    }

    @Transactional(readOnly = true)
    public TranscriptDtos.StudentProfile profile(Long userId) {
        return toProfile(requireStudent(userId));
    }

    @Transactional(readOnly = true)
    public List<Enrollment> publishedEnrollments(Long userId) {
        Student student = requireStudent(userId);
        return enrollmentRepository.findByStudentIdAndOfferingGradeStatusOrderByOfferingSemesterDescOfferingIdAsc(
                student.getId(), GradeStatus.PUBLISHED);
    }

    @Transactional(readOnly = true)
    public TranscriptDtos.Transcript transcript(Long userId, String semester) {
        Student student = requireStudent(userId);
        List<Enrollment> all = enrollmentRepository
                .findByStudentIdAndOfferingGradeStatusOrderByOfferingSemesterDescOfferingIdAsc(
                        student.getId(), GradeStatus.PUBLISHED);
        List<String> semesters = semestersOf(all);
        List<Enrollment> filtered = semester == null || semester.isBlank() ? all
                : all.stream().filter(e -> e.getOffering().getSemester().equals(semester.trim())).toList();
        return new TranscriptDtos.Transcript(
                toProfile(student), summarize(filtered), semesters, toRecords(filtered)
        );
    }

    public TranscriptDtos.StudentProfile toProfile(Student student) {
        return new TranscriptDtos.StudentProfile(
                student.getUser().getRealName(), student.getStudentNo(),
                student.getClassGroup().getName(), student.getClassGroup().getMajor().getName(),
                student.getClassGroup().getGradeYear(), student.getEnrollmentYear()
        );
    }

    public TranscriptDtos.TranscriptSummary summarize(List<Enrollment> enrollments) {
        List<BigDecimal> finals = enrollments.stream().map(Enrollment::getFinalScore)
                .filter(java.util.Objects::nonNull).toList();
        BigDecimal creditsSum = BigDecimal.ZERO;
        BigDecimal earnedCredits = BigDecimal.ZERO;
        BigDecimal weightedPoints = BigDecimal.ZERO;
        int failed = 0;
        int passed = 0;
        for (Enrollment enrollment : enrollments) {
            if (enrollment.getFinalScore() == null) {
                continue;
            }
            BigDecimal credits = enrollment.getOffering().getCourse().getCredits();
            creditsSum = creditsSum.add(credits);
            if (GradeCalculator.isPass(enrollment.getFinalScore())) {
                passed++;
                earnedCredits = earnedCredits.add(credits);
            } else {
                failed++;
            }
            BigDecimal point = enrollment.getGradePoint() == null
                    ? BigDecimal.ZERO : enrollment.getGradePoint();
            weightedPoints = weightedPoints.add(point.multiply(credits));
        }
        BigDecimal gpa = creditsSum.compareTo(BigDecimal.ZERO) == 0 ? BigDecimal.ZERO
                : weightedPoints.divide(creditsSum, 2, RoundingMode.HALF_UP);
        BigDecimal average = finals.isEmpty() ? null : GradeCalculator.average(finals);
        return new TranscriptDtos.TranscriptSummary(
                gpa.setScale(2, RoundingMode.HALF_UP), average,
                earnedCredits.setScale(1, RoundingMode.HALF_UP),
                creditsSum.setScale(1, RoundingMode.HALF_UP),
                enrollments.size(), failed, GradeCalculator.ratio(passed, enrollments.size())
        );
    }

    public List<String> semestersOf(List<Enrollment> enrollments) {
        Set<String> semesters = new LinkedHashSet<>();
        enrollments.stream()
                .map(e -> e.getOffering().getSemester())
                .sorted(Comparator.reverseOrder())
                .forEach(semesters::add);
        return new ArrayList<>(semesters);
    }

    public List<TranscriptDtos.RecordView> toRecords(List<Enrollment> enrollments) {
        return enrollments.stream().map(e -> {
            var offering = e.getOffering();
            var course = offering.getCourse();
            return new TranscriptDtos.RecordView(
                    e.getId(), course.getCode(), course.getName(), course.getCategory(), course.getCredits(),
                    offering.getSemester(), offering.getTeacher().getUser().getRealName(),
                    e.getRegularScore(), e.getExamScore(), e.getFinalScore(), e.getGradePoint(),
                    e.getLetterGrade(), e.getRemark()
            );
        }).toList();
    }
}
