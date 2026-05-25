package SingletonPattern;

public class DoubleCheckedSingleton {


    
    //volatile ensure proper visiblity accross threads

    /*
    class Singleton {
    private static volatile Singleton instance;

    private Singleton() {}

    public static Singleton getInstance() {
        if (instance == null) {
            synchronized (Singleton.class) {
                if (instance == null) {
                    instance = new Singleton();
                }
            }
        }
        return instance;
    }
}
    */
    private static volatile DoubleCheckedSingleton instance;

    private final String configurationData;

    private final long creationTime;

    private DoubleCheckedSingleton(){
        System.out.println("Initiating");
        this.configurationData = loadConfiguration();
        this.creationTime = getCreationTime();
    }

    public static DoubleCheckedSingleton getInstance(){
        // First check (without locking)
        if (instance == null) {
             // Synchronize only when instance might need to be created
            synchronized(DoubleCheckedSingleton.class){

                // Second check (with locking)
                if (instance == null) {
                    instance = new DoubleCheckedSingleton();
                }
            }
        }
        return instance;
    }

    public String loadConfiguration(){
        return "Application COnfiguration";
    }

    public long getCreationTime(){
        return creationTime;
    }


}
