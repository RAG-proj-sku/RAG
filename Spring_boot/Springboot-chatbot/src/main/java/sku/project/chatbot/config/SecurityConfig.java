package sku.project.chatbot.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.oauth2.client.userinfo.DefaultOAuth2UserService;
import org.springframework.security.oauth2.client.userinfo.OAuth2UserRequest;
import org.springframework.security.oauth2.client.userinfo.OAuth2UserService;
import org.springframework.security.oauth2.core.user.DefaultOAuth2User;
import org.springframework.security.oauth2.core.user.OAuth2User;
import org.springframework.security.web.SecurityFilterChain;

import java.util.Collections;
import java.util.Map;

@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
//                .authorizeHttpRequests(authorizeRequests ->
//                        authorizeRequests
//                                .requestMatchers("/", "/start", "/start.html", "/api/home", "/login**", "/error", "/api/user", "/chatbot", "/chat_history").permitAll()
//                                .anyRequest().authenticated()
//                )
                .oauth2Login(oauth2 ->
                        oauth2
                                .loginPage("/start")
                                .defaultSuccessUrl("/home", true)
                                .redirectionEndpoint(redirection ->
                                        redirection.baseUri("/start/oauth2/code/**")
                                )
                                .userInfoEndpoint(userInfoEndpoint ->
                                        userInfoEndpoint.userService(customOAuth2UserService())
                                )
                )
                .logout(logout ->
                        logout
                                .logoutUrl("/logout")
                                .logoutSuccessUrl("/start")
                );
        return http.build();
    }

    @Bean
    public OAuth2UserService<OAuth2UserRequest, OAuth2User> customOAuth2UserService() {
        return new DefaultOAuth2UserService() {
            @Override
            public OAuth2User loadUser(OAuth2UserRequest userRequest) {
                OAuth2User oAuth2User = super.loadUser(userRequest);
                Map<String, Object> attributes = oAuth2User.getAttributes();

                // Debug: 출력해서 확인
                System.out.println("OAuth2 User Attributes: " + attributes);

                String registrationId = userRequest.getClientRegistration().getRegistrationId();

                if ("naver".equals(registrationId)) {
                    // Naver 사용자 정보는 'response' 안에 들어있음
                    if (!attributes.containsKey("response")) {
                        throw new IllegalArgumentException("Missing attribute 'response' in attributes");
                    }
                    Map<String, Object> response = (Map<String, Object>) attributes.get("response");
                    return new DefaultOAuth2User(
                            Collections.singletonList(() -> "ROLE_USER"),
                            response,
                            "id" // Naver의 사용자 식별자 속성 이름
                    );
                } else if ("google".equals(registrationId)) {
                    // Google 사용자 정보 처리
                    return new DefaultOAuth2User(
                            Collections.singletonList(() -> "ROLE_USER"),
                            attributes,
                            "sub" // Google의 사용자 식별자 속성 이름
                    );
                } else if ("kakao".equals(registrationId)) {
                    // Kakao 사용자 정보 처리
                    if (!attributes.containsKey("id")) {
                        throw new IllegalArgumentException("Missing attribute 'id' in attributes");
                    }
                    return new DefaultOAuth2User(
                            Collections.singletonList(() -> "ROLE_USER"),
                            attributes,
                            "id" // Kakao의 사용자 식별자 속성 이름
                    );
                } else {
                    throw new IllegalArgumentException("Unknown registration ID: " + registrationId);
                }
            }
        };
    }
}