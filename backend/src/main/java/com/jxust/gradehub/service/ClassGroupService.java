package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.domain.ClassGroup;
import com.jxust.gradehub.domain.Major;
import com.jxust.gradehub.domain.Teacher;
import com.jxust.gradehub.dto.ClassDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.MajorRepository;
import com.jxust.gradehub.repository.StudentRepository;
import com.jxust.gradehub.repository.TeacherRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Locale;

@Service
@RequiredArgsConstructor
public class ClassGroupService {

    private final ClassGroupRepository classGroupRepository;
    private final MajorRepository majorRepository;
    private final TeacherRepository teacherRepository;
    private final StudentRepository studentRepository;
    private final CourseOfferingRepository offeringRepository;

    @Transactional(readOnly = true)
    public List<ClassDtos.ClassView> list(Long majorId, String keyword) {
        String query = keyword == null ? null : keyword.trim().toLowerCase(Locale.ROOT);
        return classGroupRepository.findAllByOrderByGradeYearDescCodeAsc().stream()
                .filter(group -> majorId == null || group.getMajor().getId().equals(majorId))
                .filter(group -> query == null || query.isEmpty()
                        || group.getName().toLowerCase(Locale.ROOT).contains(query)
                        || group.getCode().toLowerCase(Locale.ROOT).contains(query))
                .map(this::toView)
                .toList();
    }

    @Transactional
    public ClassDtos.ClassView create(ClassDtos.ClassRequest request) {
        String code = request.code().trim().toUpperCase(Locale.ROOT);
        if (classGroupRepository.existsByCode(code)) {
            throw new BusinessException("班级代码已存在");
        }
        ClassGroup group = new ClassGroup();
        apply(group, request, code);
        classGroupRepository.save(group);
        return toView(group);
    }

    @Transactional
    public ClassDtos.ClassView update(Long id, ClassDtos.ClassRequest request) {
        ClassGroup group = classGroupRepository.findById(id).orElseThrow(() -> new BusinessException("班级不存在"));
        String code = request.code().trim().toUpperCase(Locale.ROOT);
        if (classGroupRepository.existsByCodeAndIdNot(code, id)) {
            throw new BusinessException("班级代码已存在");
        }
        apply(group, request, code);
        return toView(group);
    }

    @Transactional
    public void delete(Long id) {
        ClassGroup group = classGroupRepository.findById(id).orElseThrow(() -> new BusinessException("班级不存在"));
        if (studentRepository.countByClassGroupId(id) > 0) {
            throw new BusinessException("该班级仍有学生，无法删除");
        }
        if (offeringRepository.existsByClassGroupId(id)) {
            throw new BusinessException("该班级已有开课记录，无法删除");
        }
        classGroupRepository.delete(group);
    }

    private void apply(ClassGroup group, ClassDtos.ClassRequest request, String code) {
        Major major = majorRepository.findById(request.majorId())
                .orElseThrow(() -> new BusinessException("所属专业不存在"));
        Teacher advisor = null;
        if (request.advisorId() != null) {
            advisor = teacherRepository.findById(request.advisorId())
                    .orElseThrow(() -> new BusinessException("班主任不存在"));
        }
        group.setCode(code);
        group.setName(request.name().trim());
        group.setMajor(major);
        group.setGradeYear(request.gradeYear());
        group.setAdvisor(advisor);
    }

    private ClassDtos.ClassView toView(ClassGroup group) {
        Teacher advisor = group.getAdvisor();
        return new ClassDtos.ClassView(
                group.getId(), group.getCode(), group.getName(), group.getMajor().getId(),
                group.getMajor().getName(), group.getGradeYear(),
                advisor == null ? null : advisor.getId(),
                advisor == null ? null : advisor.getUser().getRealName(),
                studentRepository.countByClassGroupId(group.getId())
        );
    }
}
