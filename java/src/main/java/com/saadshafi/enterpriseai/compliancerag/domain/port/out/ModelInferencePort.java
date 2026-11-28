package com.saadshafi.enterpriseai.compliancerag.domain.port.out;

import com.saadshafi.enterpriseai.compliancerag.domain.model.Prediction;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(ComplianceRequest request);
}
