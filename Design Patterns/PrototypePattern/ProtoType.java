package PrototypePattern;

public class ProtoType implements Cloneable{

    private String data;

    public ProtoType(String data) {
        this.data = data;
    }

    public ProtoType clone(){
        try {
            return(ProtoType) super.clone();
        } catch (CloneNotSupportedException e) {
            throw new RuntimeException(e);
        }
    }

    public void show(){
        System.out.println("Data: " + data);
    }
    
}
