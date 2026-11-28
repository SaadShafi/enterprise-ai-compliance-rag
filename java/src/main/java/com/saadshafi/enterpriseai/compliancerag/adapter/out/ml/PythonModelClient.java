package com.saadshafi.enterpriseai.compliancerag.adapter.out.ml;

import com.saadshafi.enterpriseai.compliancerag.domain.model.Prediction;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceRequest;
import com.saadshafi.enterpriseai.compliancerag.domain.port.out.ModelInferencePort;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.github.resilience4j.circuitbreaker.annotation.CircuitBreaker;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * Driven adapter: calls the Python model service over HTTP.
 * Circuit Breaker: when the model is down, requests fail safe to MEDIUM risk (manual review)
 * instead of failing open.
 */
@Component
public class PythonModelClient implements ModelInferencePort {

    private static final Logger LOG = LoggerFactory.getLogger(PythonModelClient.class);
    static final double FAIL_SAFE_SCORE = 0.5;

    private final RestClient client;

    public PythonModelClient(RestClient.Builder builder, MlServiceProperties properties) {
        RestClient.Builder configured = builder.baseUrl(properties.baseUrl());
        if (properties.serviceToken() != null && !properties.serviceToken().isBlank()) {
            configured = configured.defaultHeader("X-Service-Token", properties.serviceToken());
        }
        this.client = configured.build();
    }

    @Override
    @CircuitBreaker(name = "ml-service", fallbackMethod = "failSafe")
    public Prediction predict(ComplianceRequest request) {
        PredictResponse response = client.post()
                .uri("/v1/predict")
                .contentType(MediaType.APPLICATION_JSON)
                .body(new PredictRequest(request.subjectId(), request.features()))
                .retrieve()
                .body(PredictResponse.class);
        if (response == null) {
            throw new IllegalStateException("empty response from ML service");
        }
        return new Prediction(response.score(), response.reasons(), response.modelVersion());
    }

    public Prediction failSafe(ComplianceRequest request, Throwable cause) {
        LOG.warn("ML service unavailable, routing to manual review: {}", cause.getClass().getSimpleName());
        return new Prediction(FAIL_SAFE_SCORE, List.of("model unavailable: routed to manual review"), "fail-safe");
    }

    record PredictRequest(
            @JsonProperty("subject_id") String subjectId,
            @JsonProperty("features") Map<String, Double> features) {
    }

    record PredictResponse(
            @JsonProperty("score") double score,
            @JsonProperty("reasons") List<String> reasons,
            @JsonProperty("model_version") String modelVersion) {
    }
}
