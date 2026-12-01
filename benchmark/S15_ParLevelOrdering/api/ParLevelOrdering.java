/** Works out how many bottles to order to restock to par, in full cases. */
public interface ParLevelOrdering {
    int bottlesToOrder(int onHand, int parLevel, int caseSize);
}
