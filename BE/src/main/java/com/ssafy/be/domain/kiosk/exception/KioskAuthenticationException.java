package com.ssafy.be.domain.kiosk.exception;

import com.ssafy.be.global.error.exception.AuthGroupException;

public class KioskAuthenticationException extends AuthGroupException {
    public KioskAuthenticationException(String message) {
        super(message);
    }
}
