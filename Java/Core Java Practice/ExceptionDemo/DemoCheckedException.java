package ExceptionDemo;

import java.io.IOException;

import java.nio.file.Files;
import java.nio.file.Paths;

public class DemoCheckedException {
    
    public void readFiles(String path) throws IOException{
        //read all lines from file
        Files.readAllLines(Paths.get(path));
    }
}
