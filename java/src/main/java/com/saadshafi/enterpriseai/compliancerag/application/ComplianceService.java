package com.saadshafi.enterpriseai.compliancerag.application;

import com.saadshafi.enterpriseai.compliancerag.domain.model.Prediction;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceRequest;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceResult;
import com.saadshafi.enterpriseai.compliancerag.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.compliancerag.domain.port.in.AnalyzeComplianceUseCase;
import com.saadshafi.enterpriseai.compliancerag.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.compliancerag.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class ComplianceService implements AnalyzeComplianceUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public ComplianceService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public ComplianceResult analyze(ComplianceRequest request) {
        Prediction prediction = inference.predict(request);
        ComplianceResult result = new ComplianceResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
