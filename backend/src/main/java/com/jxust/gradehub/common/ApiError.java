package com.jxust.gradehub.common;

import java.time.LocalDateTime;
import java.util.Map;

public record ApiError(String message, Map<String, String> fieldErrors, LocalDateTime timestamp) {

    public static ApiError of(String message) {
        return new ApiError(message, Map.of(), LocalDateTime.now());
    }

    public static ApiError of(String message, Map<String, String> fieldErrors) {
        return new ApiError(message, fieldErrors, LocalDateTime.now());
    }
}
