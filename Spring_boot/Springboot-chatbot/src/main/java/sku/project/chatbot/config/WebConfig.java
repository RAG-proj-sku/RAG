package sku.project.chatbot.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.ViewControllerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    @Override
    public void addViewControllers(ViewControllerRegistry registry) {
        registry.addViewController("/start").setViewName("forward:/start.html");
        registry.addViewController("/home").setViewName("forward:/home.html");
        registry.addViewController("/chatbot").setViewName("forward:/chatbot.html");
        registry.addViewController("/chat_history").setViewName("forward:/chatbot_history.html");
        registry.addViewController("/logout").setViewName("forward:/logout.html");
    }
}
