package com.saadshafi.enterpriseai.compliancerag.adapter.out.rag;

import com.saadshafi.enterpriseai.compliancerag.adapter.out.ml.MlServiceProperties;
import java.util.List;
import java.util.Set;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/** Calls the Python retrieval service with server-side roles. */
@Component
public class RagClient {

    private final RestClient client;

    public RagClient(RestClient.Builder builder, MlServiceProperties properties) {
        RestClient.Builder b = builder.baseUrl(properties.baseUrl());
        if (properties.serviceToken() != null && !properties.serviceToken().isBlank()) {
            b = b.defaultHeader("X-Service-Token", properties.serviceToken());
        }
        this.client = b.build();
    }

    public RagAnswer ask(String question, Set<String> roles) {
        RagAnswer answer = client.post().uri("/v1/ask").contentType(MediaType.APPLICATION_JSON)
                .body(new AskBody(question, List.copyOf(roles))).retrieve().body(RagAnswer.class);
        if (answer == null) {
            throw new IllegalStateException("empty response from retrieval service");
        }
        return answer;
    }

    record AskBody(String question, List<String> roles) {
    }

    public record RagAnswer(String answer, List<String> citations, double confidence, boolean refused) {
    }
}
