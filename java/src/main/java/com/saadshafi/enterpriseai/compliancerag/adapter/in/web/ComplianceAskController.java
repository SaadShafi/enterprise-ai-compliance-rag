package com.saadshafi.enterpriseai.compliancerag.adapter.in.web;

import com.saadshafi.enterpriseai.compliancerag.adapter.out.rag.RagClient;
import com.saadshafi.enterpriseai.compliancerag.domain.rag.AccessPolicy;
import com.saadshafi.enterpriseai.compliancerag.domain.rag.AnswerPolicy;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.Instant;
import java.util.List;
import java.util.Set;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Policy Q&A. Access roles are derived from the JWT; the request body cannot widen them. */
@RestController
@RequestMapping("/api/v1/compliance")
public class ComplianceAskController {

    private static final Logger AUDIT = LoggerFactory.getLogger("AUDIT");

    private final RagClient rag;
    private final AccessPolicy access = new AccessPolicy();
    private final AnswerPolicy answers = new AnswerPolicy(2_000);

    public ComplianceAskController(RagClient rag) {
        this.rag = rag;
    }

    @PostMapping("/ask")
    public AnswerPolicy.PolicyAnswer ask(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody Question body) {
        List<String> identityRoles = jwt.getClaimAsStringList("roles");
        Set<String> roles = access.documentRoles(identityRoles == null ? List.of() : identityRoles);
        if (roles.isEmpty()) {
            return answers.enforce(null, List.of(), true);
        }
        RagClient.RagAnswer raw = rag.ask(body.question(), roles);
        AnswerPolicy.PolicyAnswer result = answers.enforce(raw.answer(), raw.citations(), raw.refused());
        AUDIT.info("compliance_qa at={} user={} roles={} refused={} citations={}", Instant.now(), jwt.getSubject(),
                roles, result.refused(), result.citations());
        return result;
    }

    public record Question(@NotBlank @Size(max = 1_000) String question) {
    }
}
