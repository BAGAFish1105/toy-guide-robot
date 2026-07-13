import { BrowserRouter, Route, Routes } from "react-router-dom";
import Layout from "@/components/Layout";
import AskRobot from "@/pages/AskRobot";
import ChooseToy from "@/pages/ChooseToy";
import DemoPage from "@/pages/DemoPage";
import Home from "@/pages/Home";
import HotToys from "@/pages/HotToys";
import ProductDetail from "@/pages/ProductDetail";
import RecognizeToy from "@/pages/RecognizeToy";
import NavigationPage from "@/pages/NavigationPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/navigation/:productId" element={<NavigationPage />} />
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/choose" element={<ChooseToy />} />
          <Route path="/recognize" element={<RecognizeToy />} />
          <Route path="/qa" element={<AskRobot />} />
          <Route path="/hot" element={<HotToys />} />
          <Route path="/product/:productId" element={<ProductDetail />} />
          <Route path="/demo/:productId" element={<DemoPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
