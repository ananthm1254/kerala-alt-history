use serde::{Deserialize, Serialize};

macro_rules! id {
    ($name:ident, $t:ty) => {
        #[derive(Copy, Clone, Debug, Default, Eq, PartialEq, Hash, Ord, PartialOrd, Serialize, Deserialize)]
        pub struct $name(pub $t);
        impl $name {
            /// Position in the registry's dense vector.
            pub fn ix(self) -> usize {
                self.0 as usize
            }
        }
    };
}
id!(GoodId, u16);
id!(RecipeId, u16);
id!(NeedId, u8);
id!(SectorId, u16);
id!(LabourId, u8);
id!(TalukId, u16);
id!(LeverId, u16);
