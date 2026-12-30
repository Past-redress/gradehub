package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.dto.ClassDtos;
import com.jxust.gradehub.service.ClassGroupService;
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

import java.util.List;

@RestController
@RequestMapping("/api/admin/classes")
@RequiredArgsConstructor
public class AdminClassController {

    private final ClassGroupService classGroupService;

    @GetMapping
    public List<ClassDtos.ClassView> list(@RequestParam(required = false) Long majorId,
                                          @RequestParam(required = false) String keyword) {
        return classGroupService.list(majorId, keyword);
    }

    @PostMapping
    public ClassDtos.ClassView create(@Valid @RequestBody ClassDtos.ClassRequest request) {
        return classGroupService.create(request);
    }

    @PutMapping("/{id}")
    public ClassDtos.ClassView update(@PathVariable Long id, @Valid @RequestBody ClassDtos.ClassRequest request) {
        return classGroupService.update(id, request);
    }

    @DeleteMapping("/{id}")
    public CommonDtos.Message delete(@PathVariable Long id) {
        classGroupService.delete(id);
        return new CommonDtos.Message("班级已删除");
    }
}
