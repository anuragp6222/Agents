package Exception_Chaining;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;

public class DemoExceptionChaining {
    
    //without Exception Chaining 

    public void readData(){
        try{
            Files.readAllLines(Paths.get("data.txt"));
        }catch(IOException e){
            throw new RuntimeException("Failed to read data");
            //Here Original Exception IOException is Lost  since e is ignored.... 
            //and we created a new Exception with following message.
        }
        

    }

    public void readData2(){
        try{
            Files.readAllLines(Paths.get("data.txt"));
        }catch(IOException e){
            throw new RuntimeException("Failed to read data",e);
            //now both The following work
            //public RuntimeException(String message, Throwable cause)
        }
        

    }


    
}
