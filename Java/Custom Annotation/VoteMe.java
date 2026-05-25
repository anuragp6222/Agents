package Demo;


public class VoteMe {
   
    @InvalidAge(minAge = 18)
    public void check(int age) throws Exception{
        Class cls = this.getClass();
        InvalidAge i = cls.getMethod("check", int.class).getAnnotation(InvalidAge.class);
        
        if (age < i.minAge()) {
            System.out.println("Invalid Age");
        }else{
            System.out.println("Eligible");
        }
    }
    public static void main(String[] args) throws Exception {
        VoteMe abc = new VoteMe();
        abc.check(19);
    }
}
