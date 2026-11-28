package com.saadshafi.enterpriseai.compliancerag.adapter.out.ml;

import jakarta.validation.constraints.NotBlank;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

/** Connection settings for the Python model service. Secrets come from the environment only. */
@Validated
@ConfigurationProperties(prefix = "ml-service")
public record MlServiceProperties(@NotBlank String baseUrl, String serviceToken) {

    @Override
    public String toString() {
        return "MlServiceProperties[baseUrl=" + baseUrl + ", serviceToken=****]";
    }
}
