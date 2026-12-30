package com.jxust.gradehub.controller;

import com.jxust.gradehub.dto.AnalyticsDtos;
import com.jxust.gradehub.dto.DashboardDtos;
import com.jxust.gradehub.service.AnalyticsService;
import com.jxust.gradehub.service.DashboardService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/admin")
@RequiredArgsConstructor
public class AdminDashboardController {

    private final DashboardService dashboardService;
    private final AnalyticsService analyticsService;

    @GetMapping("/dashboard")
    public DashboardDtos.AdminDashboard dashboard() {
        return dashboardService.adminDashboard();
    }

    @GetMapping("/analytics")
    public AnalyticsDtos.AdminAnalytics analytics() {
        return analyticsService.adminAnalytics();
    }
}
