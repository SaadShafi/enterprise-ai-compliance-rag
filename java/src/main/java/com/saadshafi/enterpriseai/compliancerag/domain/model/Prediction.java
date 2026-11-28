package com.saadshafi.enterpriseai.compliancerag.domain.model;

import java.util.List;

/** Raw model output, before business policy is applied. */
public record Prediction(double score, List<String> reasons, String modelVersion) {

    public Prediction {
        if (Double.isNaN(score) || score < 0.0 || score > 1.0) {
            throw new IllegalArgumentException("score must be within [0, 1]");
        }
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
