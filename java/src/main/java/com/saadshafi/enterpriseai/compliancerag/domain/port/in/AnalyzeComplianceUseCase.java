package com.saadshafi.enterpriseai.compliancerag.domain.port.in;

import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceRequest;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeComplianceUseCase {

    ComplianceResult analyze(ComplianceRequest request);
}
