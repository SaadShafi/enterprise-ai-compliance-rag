package com.saadshafi.enterpriseai.compliancerag.domain.policy;

import com.saadshafi.enterpriseai.compliancerag.domain.model.RiskLevel;

/**
 * Strategy for turning a score into a business decision. Thresholds are configuration,
 * so risk owners can tune them without a code change.
 */
public final class RiskPolicy {

    private final double mediumThreshold;
    private final double highThreshold;

    public RiskPolicy(double mediumThreshold, double highThreshold) {
        if (mediumThreshold < 0 || highThreshold > 1 || mediumThreshold >= highThreshold) {
            throw new IllegalArgumentException("require 0 <= medium < high <= 1");
        }
        this.mediumThreshold = mediumThreshold;
        this.highThreshold = highThreshold;
    }

    public RiskLevel classify(double score) {
        if (score >= highThreshold) {
            return RiskLevel.HIGH;
        }
        if (score >= mediumThreshold) {
            return RiskLevel.MEDIUM;
        }
        return RiskLevel.LOW;
    }
}
