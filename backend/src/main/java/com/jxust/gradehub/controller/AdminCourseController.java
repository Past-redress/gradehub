package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.dto.CourseDtos;
import com.jxust.gradehub.service.CourseService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/admin/courses")
@RequiredArgsConstructor
public class AdminCourseController {

    private final CourseService courseService;

    @GetMapping
    public List<CourseDtos.CourseView> list() {
        return courseService.list();
    }

    @PostMapping
    public CourseDtos.CourseView create(@Valid @RequestBody CourseDtos.CourseRequest request) {
        return courseService.create(request);
    }

    @PutMapping("/{id}")
    public CourseDtos.CourseView update(@PathVariable Long id, @Valid @RequestBody CourseDtos.CourseRequest request) {
        return courseService.update(id, request);
    }

    @DeleteMapping("/{id}")
    public CommonDtos.Message delete(@PathVariable Long id) {
        courseService.delete(id);
        return new CommonDtos.Message("课程已删除");
    }
}
