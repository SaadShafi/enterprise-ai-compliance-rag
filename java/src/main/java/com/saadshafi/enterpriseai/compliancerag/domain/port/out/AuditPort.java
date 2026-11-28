package com.saadshafi.enterpriseai.compliancerag.domain.port.out;

import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceRequest;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(ComplianceRequest request, ComplianceResult result);
}
