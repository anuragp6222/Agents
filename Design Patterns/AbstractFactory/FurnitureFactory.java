package AbstractFactory;

//Factory of Factory -> We have 2 Other Factory Which is ModernFurnitureFactory and LegacyFurnitureFactory
public interface FurnitureFactory {

    Chair createChair();
    Sofa createSofa();
    
} 
