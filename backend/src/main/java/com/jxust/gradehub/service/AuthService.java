package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.common.CommonDtos;
import com.jxust.gradehub.domain.User;
import com.jxust.gradehub.dto.AuthDtos;
import com.jxust.gradehub.repository.UserRepository;
import com.jxust.gradehub.security.AuthUser;
import com.jxust.gradehub.security.TokenService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
public class AuthService {

    private static final Pattern PASSWORD_PATTERN = Pattern.compile("^(?=.*[A-Za-z])(?=.*\\d).{6,50}$");

    private final UserRepository userRepository;
    private final TokenService tokenService;
    private final PasswordEncoder passwordEncoder;

    @Transactional
    public AuthDtos.LoginResponse login(AuthDtos.LoginRequest request) {
        String username = request.username().trim();
        User user = userRepository.findByUsername(username)
                .orElseThrow(() -> new BusinessException(HttpStatus.UNAUTHORIZED, "用户名或密码错误"));
        if (!Boolean.TRUE.equals(user.getEnabled())) {
            throw new BusinessException(HttpStatus.FORBIDDEN, "账号已停用，请联系教务管理员");
        }
        if (!passwordEncoder.matches(request.password(), user.getPasswordHash())) {
            throw new BusinessException(HttpStatus.UNAUTHORIZED, "用户名或密码错误");
        }
        user.setLastLoginAt(LocalDateTime.now());
        String token = tokenService.issue(user);
        return new AuthDtos.LoginResponse(token, AuthDtos.UserInfo.from(user));
    }

    @Transactional(readOnly = true)
    public AuthDtos.UserInfo me(Long userId) {
        User user = userRepository.findById(userId)
                .orElseThrow(() -> new BusinessException(HttpStatus.UNAUTHORIZED, "用户不存在"));
        return AuthDtos.UserInfo.from(user);
    }

    @Transactional
    public void logout(String authorizationHeader) {
        tokenService.revoke(extractToken(authorizationHeader));
    }

    @Transactional
    public CommonDtos.Message changePassword(AuthUser principal, AuthDtos.ChangePasswordRequest request) {
        User user = userRepository.findById(principal.id())
                .orElseThrow(() -> new BusinessException(HttpStatus.UNAUTHORIZED, "用户不存在"));
        if (!passwordEncoder.matches(request.oldPassword(), user.getPasswordHash())) {
            throw new BusinessException("原密码不正确");
        }
        if (!PASSWORD_PATTERN.matcher(request.newPassword()).matches()) {
            throw new BusinessException("新密码需为 6-50 位，且同时包含字母和数字");
        }
        if (passwordEncoder.matches(request.newPassword(), user.getPasswordHash())) {
            throw new BusinessException("新密码不能与原密码相同");
        }
        user.setPasswordHash(passwordEncoder.encode(request.newPassword()));
        tokenService.revokeAll(user.getId());
        return new CommonDtos.Message("密码修改成功，请重新登录");
    }

    public static String extractToken(String authorizationHeader) {
        if (authorizationHeader == null || !authorizationHeader.startsWith("Bearer ")) {
            return null;
        }
        return authorizationHeader.substring(7).trim();
    }
}
