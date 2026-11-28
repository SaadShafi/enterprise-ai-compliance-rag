package com.saadshafi.enterpriseai.compliancerag.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record ComplianceResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public ComplianceResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
