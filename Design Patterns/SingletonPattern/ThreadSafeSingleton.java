package SingletonPattern;

import java.sql.Connection;

public class ThreadSafeSingleton {

    /*

    private static Singleton instance;

    private Singleton() {}

    public static synchronized Singleton getInstance() {
        if (instance == null) {
            instance = new Singleton();
        }
        return instance;
    }
    
    */
    
    private static ThreadSafeSingleton instance;

    private Connection connection;

    private ThreadSafeSingleton(){
        System.out.println("Createding ThreadSafeSingleton inctance");
        try {
            Thread.sleep(1000);
            this.connection=createdConnection();
        } catch (Exception e) {
           Thread.currentThread().interrupt();
        }

    
    }

    //getInstance Should be synchronized
    public static synchronized ThreadSafeSingleton getInstance(){
        if (instance == null) {
            instance = new ThreadSafeSingleton();
        }
        return instance;
    }

    private Connection createdConnection() {
        System.out.println("Database connection established");
        return null;
    }

    public Connection getConnection(){
        return connection;
    }

    
}
