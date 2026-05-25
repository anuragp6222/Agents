package AbstractFactory;

public class App {
public static void main(String[] args) {
        FurnitureFactory factory = new ModernFurnitureFactory();
    Chair chair = factory.createChair();

    Sofa sofa = factory.createSofa();

    chair.sit();
    sofa.lie();
}


}
