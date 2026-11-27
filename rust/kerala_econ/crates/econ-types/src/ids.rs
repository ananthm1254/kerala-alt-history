use serde::{Deserialize, Serialize};

macro_rules! id {
    ($name:ident, $t:ty) => {
        #[derive(Copy, Clone, Debug, Eq, PartialEq, Hash, Ord, PartialOrd, Serialize, Deserialize)]
        pub struct $name(pub $t);
    };
}
id!(GoodId, u16);
id!(RecipeId, u16);
id!(NeedId, u8);
id!(SectorId, u8);
id!(TalukId, u16);
id!(LeverId, u16);
