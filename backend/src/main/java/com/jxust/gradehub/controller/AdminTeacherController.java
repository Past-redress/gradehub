package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.dto.TeacherDtos;
import com.jxust.gradehub.service.TeacherService;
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
@RequestMapping("/api/admin/teachers")
@RequiredArgsConstructor
public class AdminTeacherController {

    private final TeacherService teacherService;

    @GetMapping
    public List<TeacherDtos.TeacherView> list() {
        return teacherService.list();
    }

    @PostMapping
    public TeacherDtos.TeacherView create(@Valid @RequestBody TeacherDtos.TeacherCreateRequest request) {
        return teacherService.create(request);
    }

    @PutMapping("/{id}")
    public TeacherDtos.TeacherView update(@PathVariable Long id,
                                          @Valid @RequestBody TeacherDtos.TeacherUpdateRequest request) {
        return teacherService.update(id, request);
    }

    @DeleteMapping("/{id}")
    public CommonDtos.Message delete(@PathVariable Long id) {
        teacherService.delete(id);
        return new CommonDtos.Message("教师已删除");
    }

    @PostMapping("/{id}/reset-password")
    public CommonDtos.Message resetPassword(@PathVariable Long id) {
        return teacherService.resetPassword(id);
    }
}
