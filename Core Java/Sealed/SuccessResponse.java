package Sealed;

public final class SuccessResponse implements ApiResponse{
    private String message;
    private Object data;

    public SuccessResponse(String message, Object data) {
        this.message = message;
        this.data = data;
    }
    
}
