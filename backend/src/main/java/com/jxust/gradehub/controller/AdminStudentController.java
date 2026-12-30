package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.common.PageResult;
import com.jxust.gradehub.dto.StudentDtos;
import com.jxust.gradehub.service.StudentService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/admin/students")
@RequiredArgsConstructor
public class AdminStudentController {

    private final StudentService studentService;

    @GetMapping
    public PageResult<StudentDtos.StudentView> list(@RequestParam(required = false) String keyword,
                                                    @RequestParam(required = false) Long majorId,
                                                    @RequestParam(required = false) Long classId,
                                                    @RequestParam(required = false) Integer page,
                                                    @RequestParam(required = false) Integer size) {
        return studentService.list(keyword, majorId, classId, page, size);
    }

    @PostMapping
    public StudentDtos.StudentView create(@Valid @RequestBody StudentDtos.StudentCreateRequest request) {
        return studentService.create(request);
    }

    @PutMapping("/{id}")
    public StudentDtos.StudentView update(@PathVariable Long id,
                                          @Valid @RequestBody StudentDtos.StudentUpdateRequest request) {
        return studentService.update(id, request);
    }

    @DeleteMapping("/{id}")
    public CommonDtos.Message delete(@PathVariable Long id) {
        studentService.delete(id);
        return new CommonDtos.Message("学生已删除");
    }

    @PostMapping("/{id}/reset-password")
    public CommonDtos.Message resetPassword(@PathVariable Long id) {
        return studentService.resetPassword(id);
    }
}
