package Sealed;

public sealed interface ApiResponse permits SuccessResponse, ErrorResponse, ValidationErrorResponse{
    //This ensures only these three response types exist. -> No other then these three classes can extend it

    /*
    
    Now nobody can do this:

    class RandomResponse implements ApiResponse {}

    Compile Time Error


    */
    
}
