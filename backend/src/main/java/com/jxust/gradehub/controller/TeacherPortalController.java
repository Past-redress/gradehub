package com.jxust.gradehub.controller;

import com.jxust.gradehub.dto.DashboardDtos;
import com.jxust.gradehub.dto.GradeDtos;
import com.jxust.gradehub.dto.OfferingDtos;
import com.jxust.gradehub.security.AuthUser;
import com.jxust.gradehub.service.DashboardService;
import com.jxust.gradehub.service.GradeService;
import com.jxust.gradehub.service.OfferingService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/teacher")
@RequiredArgsConstructor
public class TeacherPortalController {

    private final DashboardService dashboardService;
    private final OfferingService offeringService;
    private final GradeService gradeService;

    @GetMapping("/dashboard")
    public DashboardDtos.TeacherDashboard dashboard(@AuthenticationPrincipal AuthUser principal) {
        return dashboardService.teacherDashboard(principal);
    }

    @GetMapping("/offerings")
    public List<OfferingDtos.OfferingView> offerings(@AuthenticationPrincipal AuthUser principal) {
        return offeringService.listForTeacher(principal);
    }

    @GetMapping("/offerings/{id}/grades")
    public GradeDtos.GradeSheet grades(@AuthenticationPrincipal AuthUser principal, @PathVariable Long id) {
        return gradeService.getTeacherSheet(principal, id);
    }

    @PutMapping("/offerings/{id}/grades")
    public GradeDtos.GradeSheet saveGrades(@AuthenticationPrincipal AuthUser principal, @PathVariable Long id,
                                           @Valid @RequestBody GradeDtos.GradeSaveRequest request) {
        return gradeService.saveGrades(principal, id, request);
    }

    @PostMapping("/offerings/{id}/submit")
    public GradeDtos.GradeSheet submit(@AuthenticationPrincipal AuthUser principal, @PathVariable Long id) {
        return gradeService.submitGrades(principal, id);
    }
}
