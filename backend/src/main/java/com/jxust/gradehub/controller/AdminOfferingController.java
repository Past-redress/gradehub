package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.domain.GradeStatus;
import com.jxust.gradehub.dto.GradeDtos;
import com.jxust.gradehub.dto.OfferingDtos;
import com.jxust.gradehub.service.GradeService;
import com.jxust.gradehub.service.OfferingService;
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
@RequestMapping("/api/admin/offerings")
@RequiredArgsConstructor
public class AdminOfferingController {

    private final OfferingService offeringService;
    private final GradeService gradeService;

    @GetMapping
    public List<OfferingDtos.OfferingView> list(@RequestParam(required = false) String keyword,
                                                @RequestParam(required = false) String semester,
                                                @RequestParam(required = false) Long teacherId,
                                                @RequestParam(required = false) Long majorId,
                                                @RequestParam(required = false) Long classId,
                                                @RequestParam(required = false) Long courseId,
                                                @RequestParam(required = false) GradeStatus gradeStatus) {
        return offeringService.list(keyword, semester, teacherId, majorId, classId, courseId, gradeStatus);
    }

    @GetMapping("/{id}")
    public OfferingDtos.OfferingView get(@PathVariable Long id) {
        return offeringService.getView(id);
    }

    @PostMapping
    public OfferingDtos.OfferingView create(@Valid @RequestBody OfferingDtos.OfferingCreateRequest request) {
        return offeringService.create(request);
    }

    @PutMapping("/{id}")
    public OfferingDtos.OfferingView update(@PathVariable Long id,
                                            @Valid @RequestBody OfferingDtos.OfferingUpdateRequest request) {
        return offeringService.update(id, request);
    }

    @DeleteMapping("/{id}")
    public CommonDtos.Message delete(@PathVariable Long id) {
        offeringService.delete(id);
        return new CommonDtos.Message("教学班已删除");
    }

    @PostMapping("/{id}/sync-students")
    public OfferingDtos.SyncResult syncStudents(@PathVariable Long id) {
        return offeringService.syncStudents(id);
    }

    @GetMapping("/{id}/grades")
    public GradeDtos.GradeSheet grades(@PathVariable Long id) {
        return gradeService.getSheet(id);
    }

    @PostMapping("/{id}/publish")
    public GradeDtos.GradeSheet publish(@PathVariable Long id) {
        return gradeService.publish(id);
    }

    @PostMapping("/{id}/reopen")
    public GradeDtos.GradeSheet reopen(@PathVariable Long id) {
        return gradeService.reopen(id);
    }
}
