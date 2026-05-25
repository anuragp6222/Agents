public interface InterfaceDemo {

     // implicitly public abstract
    void retry();

    default void logRetry(){
        System.out.println("Retrying");
    }

    static void validate(){
        System.out.println("Validating...");
    }
    
    /*
    
Before Java 8 → only abstract methods.

Java 8 → default & static methods.

Java 9 → private methods allowed.

    */


    // implicitly public static final
    int x = 10;  
}
