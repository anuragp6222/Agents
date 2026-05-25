package SingletonPattern.BreakingSingleton;

import java.io.Serializable;


/*

1. Using Serialization


public class Person {
    

    private static Person instance;

    private Person(){
        
    }

    public static Person getInstance(){
        if (instance == null) {
            instance = new Person();
        }
        return instance;
    }
    
    
}



2. Using Serialization and Deserialization

public class Person implements Serializable{

    private static Person instance = new Person();

    private Person() {

    }

    public static Person getInstance() {
        return instance;
    }

     
    // protected Object readResolve() {
    //     return instance;
    // }

   

    }
 */

//3. USing Cloning

public class Person implements Cloneable{

    private static Person instance = new Person();

    private Person(){}

    public static Person getInstance(){
        return instance;
    }

    
    @Override
    protected Object clone() throws CloneNotSupportedException {
        return super.clone(); // -> Create new Object
        //throw new CloneNotSupportedException("Singleton cannot be cloned");
        //return instance;
    }

    
}
