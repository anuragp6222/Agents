package ExceptionDemo;

import java.io.IOException;

public class App {
    public static void main(String[] args) throws IOException  {
        DemoUncheckedException exception1 = new DemoUncheckedException();
        exception1.divide(10, 0);

        DemoCheckedException exception2 = new DemoCheckedException();
        String path = "abcd";
        //if you cann't hadle them then they cause error 
        //to handle them add throws IOException -> OtherWise Cause Error Or Can use try and catch block
        exception2.readFiles(path);
    }
}
