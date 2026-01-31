package com.ssafy.be.global.config;

import com.ssafy.be.domain.kiosk.interceptor.KioskInterceptor;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
@RequiredArgsConstructor
public class WebConfig implements WebMvcConfigurer {

    private final KioskInterceptor kioskInterceptor;

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(kioskInterceptor)
                .addPathPatterns("/kiosk/**");
                // .excludePathPatterns("/kiosk/auth/**"); // 필요한 경우 추가
    }
}
