package com.saadshafi.enterpriseai.compliancerag.domain.rag;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import org.junit.jupiter.api.Test;

class RagPoliciesTest {

    @Test
    void mapsIdentityRolesAndIgnoresUnknown() {
        var policy = new AccessPolicy();
        assertThat(policy.documentRoles(List.of("SUPPORT_AGENT", "HACKER"))).containsExactly("support");
        assertThat(policy.documentRoles(List.of("COMPLIANCE_OFFICER"))).containsExactlyInAnyOrder("compliance", "staff");
        assertThat(policy.documentRoles(null)).isEmpty();
    }

    @Test
    void uncitedAnswersBecomeRefusals() {
        var policy = new AnswerPolicy(200);
        assertThat(policy.enforce("Every year.", List.of(), false).refused()).isTrue();
        var ok = policy.enforce("Every year [POL-KYC §Periodic review]", List.of("[POL-KYC §Periodic review]"), false);
        assertThat(ok.refused()).isFalse();
        assertThat(policy.enforce("x".repeat(500), List.of("c"), false).text()).hasSize(200);
    }
}
