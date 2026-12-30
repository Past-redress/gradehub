package com.jxust.gradehub.controller;

import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.dto.AuthDtos;
import com.jxust.gradehub.security.AuthUser;
import com.jxust.gradehub.service.AuthService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    @PostMapping("/login")
    public AuthDtos.LoginResponse login(@Valid @RequestBody AuthDtos.LoginRequest request) {
        return authService.login(request);
    }

    @GetMapping("/me")
    public AuthDtos.UserInfo me(@AuthenticationPrincipal AuthUser principal) {
        return authService.me(principal.id());
    }

    @PostMapping("/logout")
    public CommonDtos.Message logout(@RequestHeader(value = "Authorization", required = false) String authorization) {
        authService.logout(authorization);
        return new CommonDtos.Message("已安全退出");
    }

    @PutMapping("/password")
    public CommonDtos.Message changePassword(@AuthenticationPrincipal AuthUser principal,
                                             @Valid @RequestBody AuthDtos.ChangePasswordRequest request) {
        return authService.changePassword(principal, request);
    }
}
