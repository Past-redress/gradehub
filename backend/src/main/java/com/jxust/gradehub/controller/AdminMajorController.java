package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.dto.MajorDtos;
import com.jxust.gradehub.service.MajorService;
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
@RequestMapping("/api/admin/majors")
@RequiredArgsConstructor
public class AdminMajorController {

    private final MajorService majorService;

    @GetMapping
    public List<MajorDtos.MajorView> list() {
        return majorService.list();
    }

    @PostMapping
    public MajorDtos.MajorView create(@Valid @RequestBody MajorDtos.MajorRequest request) {
        return majorService.create(request);
    }

    @PutMapping("/{id}")
    public MajorDtos.MajorView update(@PathVariable Long id, @Valid @RequestBody MajorDtos.MajorRequest request) {
        return majorService.update(id, request);
    }

    @DeleteMapping("/{id}")
    public CommonDtos.Message delete(@PathVariable Long id) {
        majorService.delete(id);
        return new CommonDtos.Message("专业已删除");
    }
}
