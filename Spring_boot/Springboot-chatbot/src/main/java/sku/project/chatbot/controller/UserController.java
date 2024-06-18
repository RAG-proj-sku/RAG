package sku.project.chatbot.controller;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.security.oauth2.core.user.OAuth2User;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
public class UserController {

    @GetMapping("/api/user")
    public Map<String, Object> user(@AuthenticationPrincipal OAuth2User principal, OAuth2AuthenticationToken authentication) {
        if (principal == null) {
            return Map.of("error", "User not authenticated");
        }

        String registrationId = authentication.getAuthorizedClientRegistrationId();
        Map<String, Object> attributes = principal.getAttributes();
        if ("google".equals(registrationId)) {
            return Map.of(
                    "id", attributes.get("sub"),
                    "name", attributes.get("name"),
                    "picture", attributes.get("picture")
            );
        } else if ("naver".equals(registrationId)) {
            // Debug: 출력해서 확인
            System.out.println("Naver User Attributes: " + attributes);

            // 최상위에 속성이 있다고 가정
            return Map.of(
                    "id", attributes.get("id"),
                    "name", attributes.get("nickname"),
                    "picture", attributes.get("profile_image")
            );
        } else if ("kakao".equals(registrationId)) {
            if (attributes.containsKey("kakao_account")) {
                Map<String, Object> kakaoAccount = (Map<String, Object>) attributes.get("kakao_account");
                Map<String, Object> profile = (Map<String, Object>) kakaoAccount.get("profile");
                return Map.of(
                        "id", attributes.get("id"),
                        "name", profile.get("nickname"),
                        "picture", profile.get("profile_image_url")
                );
            } else {
                return Map.of("error", "No kakao_account attribute in Kakao user info");
            }
        } else {
            return Map.of("error", "Unknown registration ID: " + registrationId);
        }
    }
}
