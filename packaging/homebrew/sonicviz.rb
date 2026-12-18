class Sonicviz < Formula
  include Language::Python::Virtualenv

  desc "Terminal and graphical audio visualizer powered by CAVA"
  homepage "https://github.com/Bot0m/sonicviz"
  url "https://github.com/Bot0m/sonicviz/releases/download/v0.4.0/sonicviz-0.4.0-macos-arm64.tar.gz"
  version "0.4.0"
  sha256 "6e25c2932578fd7d1ba581c706a487ac3574532f3d4f45a119b9ba5066347a34"
  license "MIT"

  depends_on arch: :arm64
  depends_on "cava"
  depends_on :macos
  depends_on "python@3.11"
  on_macos do
    depends_on macos: :sonoma
  end

  resource "pygame-ce" do
    url "https://files.pythonhosted.org/packages/97/9b/884fb7367951e74e7f77061bb08e893272794c07b1212dc61ba258c3c71e/pygame_ce-2.5.8-cp311-cp311-macosx_10_11_universal2.whl", using: :nounzip
    sha256 "9e98223c8874177c8441923a8f60da76b1de9d7f2450602a4c7ef24c15e84f1a"
  end

  resource "moderngl" do
    url "https://files.pythonhosted.org/packages/8b/3a/1c74417eb1ebac1b777d3b6168743092fa013e3e75565f86211d1b5d7bd3/moderngl-5.13.0-cp311-cp311-macosx_11_0_arm64.whl", using: :nounzip
    sha256 "7cd9a6bf7274c3b3618b7fdffe52175201c194eba0ffd95fcdd7ed8de5d99dbb"
  end

  resource "glcontext" do
    url "https://files.pythonhosted.org/packages/36/61/499b96965faf31f9d5aa809a72b5399685f72d5be20b56cd4e3662e306e7/glcontext-3.3.0-cp311-cp311-macosx_11_0_arm64.whl", using: :nounzip
    sha256 "efa6acba3940b0025f9d57e999003ead152922ee0fe895c28dcf942d58bc7f90"
  end

  def install
    odie "SonicViz requires macOS 14.2 or newer for audio taps" if MacOS.version < MacOSVersion.new("14.2")
    python = formula_opt_bin("python@3.11")/"python3.11"
    virtualenv_create(libexec, python.to_s, system_site_packages: false)
    ENV["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    resources.each do |r|
      r.stage do
        system python, "-m", "pip", "--python=#{libexec}/bin/python", "install",
               "--no-deps", "--no-index", Dir["*.whl"].fetch(0)
      end
    end
    system python, "-m", "pip", "--python=#{libexec}/bin/python", "install",
           "--no-deps", "--no-index", buildpath/"sonicviz-0.4.0-py3-none-any.whl"
    bin.install_symlink libexec/"bin/sonicviz"
    pkgshare.install "LICENSE", "THIRD_PARTY_NOTICES.md", "README.md", "README.fr.md",
                     "sonicviz-0.4.0.tar.gz"
  end

  def caveats
    <<~EOS
      Run sonicviz for the terminal, or sonicviz --graphics for a window.
      Allow your terminal to record system audio in macOS Privacy & Security.
      Press h for keyboard help. Graphical slot 2 is reserved in this release.
      Initial support: macOS 14.2+ on Apple Silicon.
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/sonicviz --version")
    assert_match "--graphics", shell_output("#{bin}/sonicviz --help")
    system libexec/"bin/python", "-c", <<~PYTHON
      from pathlib import Path
      from sonicviz.state import VISUALS
      from sonicviz.terminal import TerminalState, render
      assert 2 not in VISUALS
      state = TerminalState(Path("test-preferences.json"))
      state.handle("right")
      assert state.settings["bar_width"] == 3
      assert render(state, [0.5] * 64, 0, 79, 24).width == 79
    PYTHON
  end
end
