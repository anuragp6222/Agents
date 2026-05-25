package SingletonPattern;

public class BasicSingleton {
    
    //Step1: create private static instance variable

    private static BasicSingleton instance;
    

    //Instance Variable
    private String data;

    //Step 2: Constructor Should be private-- prevents instantiation from outside

    private BasicSingleton(){
        System.out.println("BAsic Singleton instance is created");
        this.data = "Initial Data";
    }

    public static BasicSingleton getInstance(){
        if (instance ==  null) {
            instance = new BasicSingleton();
        }
        return instance;
    }
}
