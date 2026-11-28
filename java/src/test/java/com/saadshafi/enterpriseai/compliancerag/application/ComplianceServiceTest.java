package com.saadshafi.enterpriseai.compliancerag.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.compliancerag.domain.model.Prediction;
import com.saadshafi.enterpriseai.compliancerag.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceRequest;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceResult;
import com.saadshafi.enterpriseai.compliancerag.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ComplianceServiceTest {

    private final List<ComplianceResult> audited = new ArrayList<>();

    private ComplianceService serviceReturning(double score) {
        return new ComplianceService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        ComplianceResult result = serviceReturning(0.93).analyze(new ComplianceRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        ComplianceResult result = serviceReturning(0.1).analyze(new ComplianceRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
