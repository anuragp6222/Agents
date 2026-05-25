package Sealed;

public final class ErrorResponse implements ApiResponse{
    private String errorMessage;

    public ErrorResponse(String errorMessage) {
        this.errorMessage = errorMessage;
    }

}
