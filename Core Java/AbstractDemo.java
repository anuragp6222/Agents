import java.sql.Driver;

public abstract class AbstractDemo {

    //protected WebDriver driver;  -> state allowed

    public AbstractDemo(){
        //Constructor Allowed
        System.out.println("Constructor Allowed");
    }

    /* 
    
    Concrete Method allowed
    public void setUp() {
        driver = DriverFactory.getDriver();
    }

    */

    // abstract method
    public abstract void executeTest();  
    
}


