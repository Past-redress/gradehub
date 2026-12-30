package com.jxust.gradehub.controller;

import com.jxust.gradehub.dto.AnalyticsDtos;
import com.jxust.gradehub.dto.DashboardDtos;
import com.jxust.gradehub.dto.TranscriptDtos;
import com.jxust.gradehub.security.AuthUser;
import com.jxust.gradehub.service.AnalyticsService;
import com.jxust.gradehub.service.DashboardService;
import com.jxust.gradehub.service.TranscriptService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/student")
@RequiredArgsConstructor
public class StudentPortalController {

    private final DashboardService dashboardService;
    private final TranscriptService transcriptService;
    private final AnalyticsService analyticsService;

    @GetMapping("/dashboard")
    public DashboardDtos.StudentDashboard dashboard(@AuthenticationPrincipal AuthUser principal) {
        return dashboardService.studentDashboard(principal);
    }

    @GetMapping("/transcript")
    public TranscriptDtos.Transcript transcript(@AuthenticationPrincipal AuthUser principal,
                                               @RequestParam(required = false) String semester) {
        return transcriptService.transcript(principal.id(), semester);
    }

    @GetMapping("/analytics")
    public AnalyticsDtos.StudentAnalytics analytics(@AuthenticationPrincipal AuthUser principal) {
        return analyticsService.studentAnalytics(principal.id());
    }
}
