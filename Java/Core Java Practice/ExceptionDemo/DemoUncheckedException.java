package ExceptionDemo;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;

public class DemoUncheckedException {
    
    public int divide(int a, int b){
        if (b == 0) {
            throw new ArithmeticException("Division By zero");
            
        }
        return a/b;
    }
}
