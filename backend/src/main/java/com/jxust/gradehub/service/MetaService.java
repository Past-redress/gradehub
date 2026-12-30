package com.jxust.gradehub.service;

import com.jxust.gradehub.dto.MetaDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.CourseRepository;
import com.jxust.gradehub.repository.MajorRepository;
import com.jxust.gradehub.repository.TeacherRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class MetaService {

    private final MajorRepository majorRepository;
    private final ClassGroupRepository classGroupRepository;
    private final TeacherRepository teacherRepository;
    private final CourseRepository courseRepository;
    private final CourseOfferingRepository offeringRepository;

    @Transactional(readOnly = true)
    public MetaDtos.OptionsResponse options() {
        var majors = majorRepository.findAllByOrderByCodeAsc().stream()
                .map(m -> new MetaDtos.MajorOption(m.getId(), m.getCode(), m.getName(), m.getCollege()))
                .toList();
        var classes = classGroupRepository.findAllByOrderByGradeYearDescCodeAsc().stream()
                .map(c -> new MetaDtos.ClassOption(c.getId(), c.getCode(), c.getName(),
                        c.getMajor().getId(), c.getMajor().getName(), c.getGradeYear()))
                .toList();
        var teachers = teacherRepository.findAllByOrderByTeacherNoAsc().stream()
                .map(t -> new MetaDtos.TeacherOption(t.getId(), t.getTeacherNo(),
                        t.getUser().getRealName(), t.getTitle()))
                .toList();
        var courses = courseRepository.findAllByOrderByCodeAsc().stream()
                .map(c -> new MetaDtos.CourseOption(c.getId(), c.getCode(), c.getName(), c.getCategory(),
                        c.getCredits(), c.getHours()))
                .toList();
        return new MetaDtos.OptionsResponse(majors, classes, teachers, courses,
                offeringRepository.findDistinctSemesters());
    }
}
