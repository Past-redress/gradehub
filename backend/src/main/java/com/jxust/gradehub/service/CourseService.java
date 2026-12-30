package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.domain.Course;
import com.jxust.gradehub.dto.CourseDtos;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.CourseRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Locale;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class CourseService {

    private static final Set<String> CATEGORIES = Set.of("必修", "选修", "实践");

    private final CourseRepository courseRepository;
    private final CourseOfferingRepository offeringRepository;

    @Transactional(readOnly = true)
    public List<CourseDtos.CourseView> list() {
        return courseRepository.findAllByOrderByCodeAsc().stream().map(this::toView).toList();
    }

    @Transactional
    public CourseDtos.CourseView create(CourseDtos.CourseRequest request) {
        String code = request.code().trim().toUpperCase(Locale.ROOT);
        if (courseRepository.existsByCode(code)) {
            throw new BusinessException("课程代码已存在");
        }
        validateCategory(request.category());
        Course course = new Course();
        apply(course, request, code);
        courseRepository.save(course);
        return toView(course);
    }

    @Transactional
    public CourseDtos.CourseView update(Long id, CourseDtos.CourseRequest request) {
        Course course = courseRepository.findById(id).orElseThrow(() -> new BusinessException("课程不存在"));
        String code = request.code().trim().toUpperCase(Locale.ROOT);
        if (courseRepository.existsByCodeAndIdNot(code, id)) {
            throw new BusinessException("课程代码已存在");
        }
        validateCategory(request.category());
        apply(course, request, code);
        return toView(course);
    }

    @Transactional
    public void delete(Long id) {
        Course course = courseRepository.findById(id).orElseThrow(() -> new BusinessException("课程不存在"));
        if (offeringRepository.existsByCourseId(id)) {
            throw new BusinessException("该课程已有开课记录，无法删除");
        }
        courseRepository.delete(course);
    }

    private void apply(Course course, CourseDtos.CourseRequest request, String code) {
        course.setCode(code);
        course.setName(request.name().trim());
        course.setCategory(request.category().trim());
        course.setCredits(request.credits());
        course.setHours(request.hours());
        course.setCollege(request.college().trim());
        course.setDescription(request.description() == null || request.description().isBlank()
                ? null : request.description().trim());
    }

    private static void validateCategory(String category) {
        if (category == null || !CATEGORIES.contains(category.trim())) {
            throw new BusinessException("课程性质只能为必修、选修或实践");
        }
    }

    private CourseDtos.CourseView toView(Course course) {
        return new CourseDtos.CourseView(course.getId(), course.getCode(), course.getName(), course.getCategory(),
                course.getCredits(), course.getHours(), course.getCollege(), course.getDescription());
    }
}
