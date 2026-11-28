package com.saadshafi.enterpriseai.compliancerag.domain.rag;

import java.util.Collection;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/** Maps identity-provider roles to document-access roles. Unknown roles grant nothing. */
public final class AccessPolicy {

    private static final Map<String, Set<String>> GRANTS = Map.of(
            "COMPLIANCE_OFFICER", Set.of("compliance", "staff"),
            "BRANCH_STAFF", Set.of("branch", "staff"),
            "SUPPORT_AGENT", Set.of("support"),
            "EMPLOYEE", Set.of("staff"));

    public Set<String> documentRoles(Collection<String> identityRoles) {
        Set<String> out = new TreeSet<>();
        if (identityRoles != null) {
            identityRoles.forEach(r -> out.addAll(GRANTS.getOrDefault(r, Set.of())));
        }
        return Set.copyOf(out);
    }
}
