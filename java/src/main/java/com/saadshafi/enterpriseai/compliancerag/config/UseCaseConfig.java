package com.saadshafi.enterpriseai.compliancerag.config;

import com.saadshafi.enterpriseai.compliancerag.application.ComplianceService;
import com.saadshafi.enterpriseai.compliancerag.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.compliancerag.domain.port.in.AnalyzeComplianceUseCase;
import com.saadshafi.enterpriseai.compliancerag.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.compliancerag.domain.port.out.ModelInferencePort;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Composition root: wires framework-free use cases to their adapters. */
@Configuration
public class UseCaseConfig {

    @Bean
    RiskPolicy riskPolicy(
            @Value("${risk.medium-threshold:0.5}") double medium,
            @Value("${risk.high-threshold:0.8}") double high) {
        return new RiskPolicy(medium, high);
    }

    @Bean
    AnalyzeComplianceUseCase analyzeComplianceUseCase(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        return new ComplianceService(inference, audit, policy);
    }
}
