package com.jxust.gradehub.service;

import com.jxust.gradehub.common.AccountConstants;
import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.domain.Major;
import com.jxust.gradehub.domain.Role;
import com.jxust.gradehub.domain.Teacher;
import com.jxust.gradehub.domain.User;
import com.jxust.gradehub.dto.TeacherDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.MajorRepository;
import com.jxust.gradehub.repository.TeacherRepository;
import com.jxust.gradehub.repository.UserRepository;
import com.jxust.gradehub.security.TokenService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Locale;

@Service
@RequiredArgsConstructor
public class TeacherService {

    private final TeacherRepository teacherRepository;
    private final UserRepository userRepository;
    private final MajorRepository majorRepository;
    private final CourseOfferingRepository offeringRepository;
    private final ClassGroupRepository classGroupRepository;
    private final PasswordEncoder passwordEncoder;
    private final TokenService tokenService;

    @Transactional(readOnly = true)
    public List<TeacherDtos.TeacherView> list() {
        return teacherRepository.findAllByOrderByTeacherNoAsc().stream().map(this::toView).toList();
    }

    @Transactional
    public TeacherDtos.TeacherView create(TeacherDtos.TeacherCreateRequest request) {
        String teacherNo = request.teacherNo().trim().toUpperCase(Locale.ROOT);
        if (teacherRepository.existsByTeacherNo(teacherNo)) {
            throw new BusinessException("教师工号已存在");
        }
        if (userRepository.existsByUsername(teacherNo)) {
            throw new BusinessException("登录账号已存在，请更换工号");
        }
        Major major = majorRepository.findById(request.majorId())
                .orElseThrow(() -> new BusinessException("所属专业不存在"));

        User user = new User();
        user.setUsername(teacherNo);
        user.setPasswordHash(passwordEncoder.encode(AccountConstants.INITIAL_PASSWORD));
        user.setRealName(request.realName().trim());
        user.setRole(Role.TEACHER);
        user.setEnabled(true);
        user.setEmail(normalize(request.email()));
        user.setPhone(normalize(request.phone()));
        userRepository.save(user);

        Teacher teacher = new Teacher();
        teacher.setUser(user);
        teacher.setTeacherNo(teacherNo);
        teacher.setGender(normalizeGender(request.gender()));
        teacher.setTitle(request.title().trim());
        teacher.setMajor(major);
        teacher.setPhone(normalize(request.phone()));
        teacher.setEmail(normalize(request.email()));
        teacher.setHireDate(request.hireDate());
        teacherRepository.save(teacher);
        return toView(teacher);
    }

    @Transactional
    public TeacherDtos.TeacherView update(Long id, TeacherDtos.TeacherUpdateRequest request) {
        Teacher teacher = teacherRepository.findById(id).orElseThrow(() -> new BusinessException("教师不存在"));
        Major major = majorRepository.findById(request.majorId())
                .orElseThrow(() -> new BusinessException("所属专业不存在"));
        User user = teacher.getUser();
        user.setRealName(request.realName().trim());
        user.setEmail(normalize(request.email()));
        user.setPhone(normalize(request.phone()));
        if (request.enabled() != null) {
            user.setEnabled(request.enabled());
            if (!request.enabled()) {
                tokenService.revokeAll(user.getId());
            }
        }
        teacher.setGender(normalizeGender(request.gender()));
        teacher.setTitle(request.title().trim());
        teacher.setMajor(major);
        teacher.setPhone(normalize(request.phone()));
        teacher.setEmail(normalize(request.email()));
        teacher.setHireDate(request.hireDate());
        return toView(teacher);
    }

    @Transactional
    public void delete(Long id) {
        Teacher teacher = teacherRepository.findById(id).orElseThrow(() -> new BusinessException("教师不存在"));
        if (offeringRepository.existsByTeacherId(id)) {
            throw new BusinessException("该教师已有教学班记录，无法删除，可停用账号");
        }
        if (classGroupRepository.existsByAdvisorId(id)) {
            throw new BusinessException("该教师仍担任班主任，无法删除");
        }
        User user = teacher.getUser();
        tokenService.revokeAll(user.getId());
        teacherRepository.delete(teacher);
        userRepository.delete(user);
    }

    @Transactional
    public CommonDtos.Message resetPassword(Long id) {
        Teacher teacher = teacherRepository.findById(id).orElseThrow(() -> new BusinessException("教师不存在"));
        User user = teacher.getUser();
        user.setPasswordHash(passwordEncoder.encode(AccountConstants.INITIAL_PASSWORD));
        tokenService.revokeAll(user.getId());
        return new CommonDtos.Message("密码已重置为初始密码 " + AccountConstants.INITIAL_PASSWORD);
    }

    private TeacherDtos.TeacherView toView(Teacher teacher) {
        User user = teacher.getUser();
        return new TeacherDtos.TeacherView(
                teacher.getId(), user.getId(), user.getUsername(), teacher.getTeacherNo(),
                user.getRealName(), teacher.getGender(), teacher.getTitle(),
                teacher.getMajor().getId(), teacher.getMajor().getName(),
                teacher.getPhone(), teacher.getEmail(), teacher.getHireDate(), user.getEnabled()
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
