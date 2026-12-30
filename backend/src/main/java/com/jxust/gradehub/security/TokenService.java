package com.jxust.gradehub.security;

import com.jxust.gradehub.domain.AuthToken;
import com.jxust.gradehub.domain.User;
import com.jxust.gradehub.repository.AuthTokenRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.Base64;
import java.util.HexFormat;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class TokenService {

    private static final SecureRandom RANDOM = new SecureRandom();

    private final AuthTokenRepository tokenRepository;

    @Value("${app.auth.token-ttl-hours:12}")
    private long tokenTtlHours;

    @Transactional
    public String issue(User user) {
        byte[] bytes = new byte[32];
        RANDOM.nextBytes(bytes);
        String rawToken = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        LocalDateTime now = LocalDateTime.now();
        tokenRepository.deleteExpired(now);

        AuthToken token = new AuthToken();
        token.setTokenHash(hash(rawToken));
        token.setUser(user);
        token.setCreatedAt(now);
        token.setExpiresAt(now.plusHours(tokenTtlHours));
        tokenRepository.save(token);
        return rawToken;
    }

    @Transactional(readOnly = true)
    public Optional<AuthUser> authenticate(String rawToken) {
        if (rawToken == null || rawToken.isBlank()) {
            return Optional.empty();
        }
        return tokenRepository.findByTokenHashAndExpiresAtAfter(hash(rawToken), LocalDateTime.now())
                .map(AuthToken::getUser)
                .filter(user -> Boolean.TRUE.equals(user.getEnabled()))
                .map(AuthUser::from);
    }

    @Transactional
    public void revoke(String rawToken) {
        if (rawToken != null && !rawToken.isBlank()) {
            tokenRepository.deleteByTokenHash(hash(rawToken));
        }
    }

    @Transactional
    public void revokeAll(Long userId) {
        tokenRepository.deleteByUserId(userId);
    }

    public static String hash(String rawToken) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(digest.digest(rawToken.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
