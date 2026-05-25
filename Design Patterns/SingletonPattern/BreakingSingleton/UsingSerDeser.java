package SingletonPattern.BreakingSingleton;

import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;

//Person Should Implement Serializable
public class UsingSerDeser {
    public static void main(String[] args) throws Exception {
        Person p1 = Person.getInstance();
        System.out.println(p1.hashCode());
        //Serialization

        ObjectOutputStream out = new ObjectOutputStream(new FileOutputStream("abc.ob"));
        out.writeObject(p1);
        out.close();
        System.out.println("--- Serialization Done ---");

        //Deserialization
        
        ObjectInputStream in = new ObjectInputStream(new FileInputStream("abc.ob"));
        Person p2 =(Person)in.readObject();
        in.close();
        System.out.println(p2.hashCode());

        System.out.println(p1 == p2);
    }

    /*
    
    TO solve this Use readResolve() -> at end of person class

    protected Object readResolve() {
        return instance;
    }
    
    Other Option is enum
    
    enum Person {
    INSTANCE;
}
    
    */
}
