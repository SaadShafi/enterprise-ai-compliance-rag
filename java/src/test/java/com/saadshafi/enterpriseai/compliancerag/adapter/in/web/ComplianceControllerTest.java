package com.saadshafi.enterpriseai.compliancerag.adapter.in.web;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.BDDMockito.given;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.saadshafi.enterpriseai.compliancerag.config.SecurityConfig;
import com.saadshafi.enterpriseai.compliancerag.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.compliancerag.domain.model.ComplianceResult;
import com.saadshafi.enterpriseai.compliancerag.domain.port.in.AnalyzeComplianceUseCase;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(ComplianceController.class)
@Import(SecurityConfig.class)
class ComplianceControllerTest {

    private static final String URL = "/api/v1/questions/analyze";
    private static final String BODY = "{\"subjectId\":\"abc-123\",\"features\":{\"amount\":950.0}}";

    @Autowired
    private MockMvc mvc;

    @MockitoBean
    private AnalyzeComplianceUseCase useCase;

    @MockitoBean
    private JwtDecoder jwtDecoder;

    @Test
    void rejectsRequestsWithoutToken() throws Exception {
        mvc.perform(post(URL).contentType(MediaType.APPLICATION_JSON).content(BODY))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void rejectsTokensWithoutScope() throws Exception {
        mvc.perform(post(URL).with(jwt()).contentType(MediaType.APPLICATION_JSON).content(BODY))
                .andExpect(status().isForbidden());
    }

    @Test
    void analyzesWithValidToken() throws Exception {
        given(useCase.analyze(any())).willReturn(
                new ComplianceResult("abc-123", 0.91, RiskLevel.HIGH, List.of("amount"), "baseline-0.1.0"));

        mvc.perform(post(URL)
                        .with(jwt().authorities(new SimpleGrantedAuthority(SecurityConfig.ANALYZE_SCOPE)))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(BODY))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.riskLevel").value("HIGH"));
    }

    @Test
    void rejectsInvalidSubjectId() throws Exception {
        String bad = "{\"subjectId\":\"<script>\",\"features\":{}}";
        mvc.perform(post(URL)
                        .with(jwt().authorities(new SimpleGrantedAuthority(SecurityConfig.ANALYZE_SCOPE)))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(bad))
                .andExpect(status().isBadRequest());
    }
}
