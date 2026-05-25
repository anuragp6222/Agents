package PrototypePattern;

public class App {
    public static void main(String[] args) {
        ProtoType oriProtoType = new ProtoType("Original Data");

        ProtoType copy1 = oriProtoType.clone();
        ProtoType copy2 = oriProtoType.clone();

        copy1.show();
        copy2.show();

        /*
How it works internally
Original Object
      ↓ clone()
Copy 1     Copy 2

👉 No constructor call again
👉 Faster object creation

-> Learn for Shallow and Deep Copy
       
public Person clone() {
Person p = (Person) super.clone(); // shallow
p.address = new Address(); // deep copy fix
return p;
            }

        */


    }
}
