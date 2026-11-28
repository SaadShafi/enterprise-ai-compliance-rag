package com.saadshafi.enterpriseai.compliancerag.adapter.out.audit;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class LoggingAuditAdapterTest {

    @Test
    void masksAllButLastFourCharacters() {
        assertThat(LoggingAuditAdapter.mask("PK1234567890")).isEqualTo("********7890");
        assertThat(LoggingAuditAdapter.mask("abc")).isEqualTo("****");
    }
}
