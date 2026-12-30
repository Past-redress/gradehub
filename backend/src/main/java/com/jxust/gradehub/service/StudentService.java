package com.jxust.gradehub.service;

import com.jxust.gradehub.common.AccountConstants;
import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.common.PageResult;
import com.jxust.gradehub.domain.ClassGroup;
import com.jxust.gradehub.domain.Role;
import com.jxust.gradehub.domain.Student;
import com.jxust.gradehub.domain.User;
import com.jxust.gradehub.dto.StudentDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.EnrollmentRepository;
import com.jxust.gradehub.repository.StudentRepository;
import com.jxust.gradehub.repository.UserRepository;
import com.jxust.gradehub.security.TokenService;
import jakarta.persistence.criteria.Join;
import jakarta.persistence.criteria.Predicate;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

@Service
@RequiredArgsConstructor
public class StudentService {

    private final StudentRepository studentRepository;
    private final UserRepository userRepository;
    private final ClassGroupRepository classGroupRepository;
    private final EnrollmentRepository enrollmentRepository;
    private final PasswordEncoder passwordEncoder;
    private final TokenService tokenService;

    @Transactional(readOnly = true)
    public PageResult<StudentDtos.StudentView> list(String keyword, Long majorId, Long classId,
                                                   Integer page, Integer size) {
        int currentPage = Math.max(page == null ? 1 : page, 1);
        int pageSize = Math.min(Math.max(size == null ? 10 : size, 1), 200);
        Pageable pageable = PageRequest.of(currentPage - 1, pageSize, Sort.by("studentNo").ascending());
        String query = keyword == null ? null : keyword.trim().toLowerCase(Locale.ROOT);

        Specification<Student> specification = (root, criteriaQuery, cb) -> {
            List<Predicate> predicates = new ArrayList<>();
            Join<Student, ClassGroup> classJoin = root.join("classGroup");
            Join<ClassGroup, com.jxust.gradehub.domain.Major> majorJoin = classJoin.join("major");
            if (query != null && !query.isEmpty()) {
                String like = "%" + query + "%";
                predicates.add(cb.or(
                        cb.like(cb.lower(root.get("studentNo")), like),
                        cb.like(cb.lower(root.get("user").get("realName")), like),
                        cb.like(cb.lower(classJoin.get("name")), like)
                ));
            }
            if (majorId != null) {
                predicates.add(cb.equal(majorJoin.get("id"), majorId));
            }
            if (classId != null) {
                predicates.add(cb.equal(classJoin.get("id"), classId));
            }
            return cb.and(predicates.toArray(new Predicate[0]));
        };

        Page<Student> result = studentRepository.findAll(specification, pageable);
        List<StudentDtos.StudentView> items = result.getContent().stream().map(this::toView).toList();
        return new PageResult<>(items, result.getTotalElements(), currentPage, pageSize, result.getTotalPages());
    }

    @Transactional
    public StudentDtos.StudentView create(StudentDtos.StudentCreateRequest request) {
        String studentNo = request.studentNo().trim();
        if (studentRepository.existsByStudentNo(studentNo)) {
            throw new BusinessException("学号已存在");
        }
        if (userRepository.existsByUsername(studentNo)) {
            throw new BusinessException("登录账号已存在，请更换学号");
        }
        ClassGroup classGroup = classGroupRepository.findById(request.classId())
                .orElseThrow(() -> new BusinessException("班级不存在"));

        User user = new User();
        user.setUsername(studentNo);
        user.setPasswordHash(passwordEncoder.encode(AccountConstants.INITIAL_PASSWORD));
        user.setRealName(request.realName().trim());
        user.setRole(Role.STUDENT);
        user.setEnabled(true);
        user.setPhone(normalize(request.phone()));
        user.setEmail(normalize(request.email()));
        userRepository.save(user);

        Student student = new Student();
        student.setUser(user);
        student.setStudentNo(studentNo);
        student.setGender(normalizeGender(request.gender()));
        student.setClassGroup(classGroup);
        student.setEnrollmentYear(request.enrollmentYear());
        student.setPhone(normalize(request.phone()));
        student.setEmail(normalize(request.email()));
        student.setStatus("在读");
        studentRepository.save(student);
        return toView(student);
    }

    @Transactional
    public StudentDtos.StudentView update(Long id, StudentDtos.StudentUpdateRequest request) {
        Student student = studentRepository.findById(id).orElseThrow(() -> new BusinessException("学生不存在"));
        ClassGroup classGroup = classGroupRepository.findById(request.classId())
                .orElseThrow(() -> new BusinessException("班级不存在"));
        User user = student.getUser();
        user.setRealName(request.realName().trim());
        user.setPhone(normalize(request.phone()));
        user.setEmail(normalize(request.email()));
        if (request.enabled() != null) {
            user.setEnabled(request.enabled());
            if (!request.enabled()) {
                tokenService.revokeAll(user.getId());
            }
        }
        student.setGender(normalizeGender(request.gender()));
        student.setClassGroup(classGroup);
        student.setEnrollmentYear(request.enrollmentYear());
        student.setPhone(normalize(request.phone()));
        student.setEmail(normalize(request.email()));
        return toView(student);
    }

    @Transactional
    public void delete(Long id) {
        Student student = studentRepository.findById(id).orElseThrow(() -> new BusinessException("学生不存在"));
        if (enrollmentRepository.existsByStudentId(id)) {
            throw new BusinessException("该学生已有选课或成绩记录，无法删除，可停用账号");
        }
        User user = student.getUser();
        tokenService.revokeAll(user.getId());
        studentRepository.delete(student);
        userRepository.delete(user);
    }

    @Transactional
    public CommonDtos.Message resetPassword(Long id) {
        Student student = studentRepository.findById(id).orElseThrow(() -> new BusinessException("学生不存在"));
        User user = student.getUser();
        user.setPasswordHash(passwordEncoder.encode(AccountConstants.INITIAL_PASSWORD));
        tokenService.revokeAll(user.getId());
        return new CommonDtos.Message("密码已重置为初始密码 " + AccountConstants.INITIAL_PASSWORD);
    }

    private StudentDtos.StudentView toView(Student student) {
        User user = student.getUser();
        ClassGroup group = student.getClassGroup();
        return new StudentDtos.StudentView(
                student.getId(), user.getId(), student.getStudentNo(), user.getRealName(),
                student.getGender(), group.getId(), group.getName(), group.getMajor().getId(),
                group.getMajor().getName(), group.getGradeYear(), student.getEnrollmentYear(),
                student.getPhone(), student.getEmail(), student.getStatus(), user.getUsername(),
                user.getEnabled()
        );
    }

    private static String normalize(String value) {
        return value == null || value.isBlank() ? null : value.trim();
    }

    private static String normalizeGender(String gender) {
        String value = gender == null ? "" : gender.trim();
        if (!"男".equals(value) && !"女".equals(value)) {
            throw new BusinessException("性别只能为男或女");
        }
        return value;
    }
}
