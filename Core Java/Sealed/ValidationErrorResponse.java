package Sealed;

import java.util.Map;

public final class ValidationErrorResponse implements ApiResponse{
    private Map<String, String> validationErrors;

    public ValidationErrorResponse(Map<String, String> validationErrors) {
        this.validationErrors = validationErrors;
    }

}
