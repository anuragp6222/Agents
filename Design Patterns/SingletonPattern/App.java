package SingletonPattern;

import java.sql.SQLException;

public class App {
    public static void main(String[] args) throws SQLException {

        //Multiple instances created for same 
        DatabaseConnection db1 = new DatabaseConnection();
        DatabaseConnection db2 = new DatabaseConnection();
        DatabaseConnection db3 = new DatabaseConnection();
        DatabaseConnection db4 = new DatabaseConnection();

        //now these four connection consuming separate resource

        System.out.println(db1==db2); //return false


        //Basic Singleton Pattern:

        BasicSingleton singleton1 = BasicSingleton.getInstance();

        BasicSingleton singleton2 = BasicSingleton.getInstance();

        System.out.println(singleton1 == singleton2);


        //ThreadSafe Singleton

        ThreadSafeSingleton threadSafeSingleton = ThreadSafeSingleton.getInstance();
        ThreadSafeSingleton threadSafeSingleton2 = ThreadSafeSingleton.getInstance();

        System.out.println(threadSafeSingleton == threadSafeSingleton2);

        //Double Checked Singleton & Bill Paugh Singleton -> Check in same way

        
        
    }
}
