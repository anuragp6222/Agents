package SingletonPattern;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

//Problem without Singleton Pattern

public class DatabaseConnection {
    

    private Connection connection;

    public DatabaseConnection() throws SQLException{
        //create new connection everytime
        this.connection = DriverManager.getConnection("jdbc:mysql://localhost:3306/mydb", "user","password");

        System.out.println("New db Connection established");
    }
    public Connection getConnection() {
        return connection;
    }

}
