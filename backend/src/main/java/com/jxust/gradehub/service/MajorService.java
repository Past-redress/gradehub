package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.domain.Major;
import com.jxust.gradehub.dto.MajorDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.MajorRepository;
import com.jxust.gradehub.repository.StudentRepository;
import com.jxust.gradehub.repository.TeacherRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class MajorService {

    private final MajorRepository majorRepository;
    private final ClassGroupRepository classGroupRepository;
    private final StudentRepository studentRepository;
    private final TeacherRepository teacherRepository;

    @Transactional(readOnly = true)
    public List<MajorDtos.MajorView> list() {
        return majorRepository.findAllByOrderByCodeAsc().stream().map(this::toView).toList();
    }

    @Transactional
    public MajorDtos.MajorView create(MajorDtos.MajorRequest request) {
        String code = request.code().trim().toUpperCase();
        String name = request.name().trim();
        if (majorRepository.existsByCode(code)) {
            throw new BusinessException("专业代码已存在");
        }
        if (majorRepository.existsByName(name)) {
            throw new BusinessException("专业名称已存在");
        }
        Major major = new Major();
        apply(major, request, code, name);
        majorRepository.save(major);
        return toView(major);
    }

    @Transactional
    public MajorDtos.MajorView update(Long id, MajorDtos.MajorRequest request) {
        Major major = majorRepository.findById(id).orElseThrow(() -> new BusinessException("专业不存在"));
        String code = request.code().trim().toUpperCase();
        String name = request.name().trim();
        if (majorRepository.existsByCodeAndIdNot(code, id)) {
            throw new BusinessException("专业代码已存在");
        }
        if (majorRepository.existsByNameAndIdNot(name, id)) {
            throw new BusinessException("专业名称已存在");
        }
        apply(major, request, code, name);
        return toView(major);
    }

    @Transactional
    public void delete(Long id) {
        Major major = majorRepository.findById(id).orElseThrow(() -> new BusinessException("专业不存在"));
        if (classGroupRepository.existsByMajorId(id)) {
            throw new BusinessException("该专业下仍有班级，无法删除");
        }
        if (teacherRepository.existsByMajorId(id)) {
            throw new BusinessException("该专业下仍有教师，无法删除");
        }
        majorRepository.delete(major);
    }

    private void apply(Major major, MajorDtos.MajorRequest request, String code, String name) {
        major.setCode(code);
        major.setName(name);
        major.setCollege(request.college().trim());
        major.setDegree(request.degree().trim());
        major.setDuration(request.duration());
        major.setDescription(normalize(request.description()));
    }

    private static String normalize(String value) {
        return value == null || value.isBlank() ? null : value.trim();
    }

    private MajorDtos.MajorView toView(Major major) {
        return new MajorDtos.MajorView(
                major.getId(), major.getCode(), major.getName(), major.getCollege(), major.getDegree(),
                major.getDuration(), major.getDescription(),
                classGroupRepository.countByMajorId(major.getId()),
                studentRepository.countByClassGroupMajorId(major.getId())
        );
    }
}
